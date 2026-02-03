// ============================================
// MÓDULO DE LISTA DE CLIENTES
// ============================================
// Maneja la tabla de clientes, paginación y acciones (desactivar)

/**
 * Clase para manejar la lista de clientes
 */
class CustomerListManager {
    constructor() {
        this.currentData = null;
        this.isStaff = window.PAGE_CONFIG?.isStaff || false;
    }

    /**
     * Inicializa el módulo
     */
    async init() {
        await this.loadCustomers();
    }

    /**
     * Carga la lista de clientes desde la API
     * @param {string|number} urlOrPage - URL completa o número de página
     */
    async loadCustomers(urlOrPage = null) {
        try {
            let fetchUrl;
            if (typeof urlOrPage === 'number') {
                const listApiUrl = window.APP_CONFIG?.urls?.customerListApi || '/customers/api/customers/';
                fetchUrl = `${listApiUrl}?page=${urlOrPage}`;
            } else {
                fetchUrl = urlOrPage || window.APP_CONFIG?.urls?.customerListApi || '/customers/api/customers/';
            }

            const response = await fetch(fetchUrl, {
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                }
            });

            if (!response.ok) throw new Error('Error al cargar datos');

            this.currentData = await response.json();
            this.renderTable(this.currentData.results);
            this.renderPagination(this.currentData);

        } catch (error) {
            console.error(error);
            document.getElementById('customersTableBody').innerHTML = `
                <tr><td colspan="5" class="text-center py-4 text-red-500">Error cargando clientes. Intente recargar.</td></tr>
            `;
        }
    }

    /**
     * Renderiza la tabla de clientes
     * @param {Array} customers - Array de clientes
     */
    renderTable(customers) {
        const tbody = document.getElementById('customersTableBody');

        if (!customers || customers.length === 0) {
            tbody.innerHTML = `<tr><td colspan="5" class="text-center py-4 text-gray-500">No hay clientes registrados.</td></tr>`;
            return;
        }

        tbody.innerHTML = customers.map(c => `
            <tr>
                <td class="whitespace-nowrap py-4 pl-4 pr-3 text-sm sm:pl-6">
                    <div class="font-medium text-gray-900">${c.company_name || (c.first_name + ' ' + c.last_name)}</div>
                    <div class="text-gray-500">${c.customer_email}</div>
                </td>
                <td class="whitespace-nowrap px-3 py-4 text-sm text-gray-500">
                    <div class="text-gray-900">${c.id_type}</div>
                    <div class="text-gray-500">${c.id_number}</div>
                </td>
                <td class="whitespace-nowrap px-3 py-4 text-sm text-gray-500">
                    <div>${c.phone_1}</div>
                    ${c.website ? `<a href="${c.website}" target="_blank" class="text-blue-600 hover:text-blue-900">Web</a>` : ''}
                </td>
                <td class="whitespace-nowrap px-3 py-4 text-sm text-gray-500">
                    <div>${c.location.address}</div>
                    <div class="text-xs text-gray-400">${c.city_display}</div>
                </td>
                <td class="relative whitespace-nowrap py-4 pl-3 pr-4 text-right text-sm font-medium sm:pr-6 space-x-2">
                    <a href="/customers/detail/${c.id}/" class="text-blue-600 hover:text-blue-900">Ver</a>
                    ${this.isStaff ? `
                        <a href="/customers/edit/${c.id}/" class="text-indigo-600 hover:text-indigo-900 ml-2">Editar</a>
                        <button onclick="window.customerListManager.deactivateCustomer('${c.id}')" class="text-red-600 hover:text-red-900 ml-2">Desactivar</button>
                    ` : ''}
                </td>
            </tr>
        `).join('');
    }

    /**
     * Renderiza los controles de paginación
     * @param {Object} data - Datos de paginación
     */
    renderPagination(data) {
        let paginationDiv = document.getElementById('paginationControls');
        if (!paginationDiv) {
            paginationDiv = document.createElement('div');
            paginationDiv.id = 'paginationControls';
            paginationDiv.className = 'mt-4 flex items-center justify-between border-t border-gray-200 bg-white px-4 py-3 sm:px-6';
            document.querySelector('.mt-8.flex.flex-col').appendChild(paginationDiv);
        }

        // Generate page number sequence
        let pageButtons = '';
        for (let i = 1; i <= data.total_pages; i++) {
            const isActive = i === data.current_page;
            pageButtons += `
                <button onclick="window.customerListManager.loadCustomers(${i})" 
                    class="relative inline-flex items-center px-4 py-2 text-sm font-semibold ${isActive ? 'z-10 bg-blue-600 text-white focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600' : 'text-gray-900 ring-1 ring-inset ring-gray-300 hover:bg-gray-50 focus:z-20 focus:outline-offset-0'}">
                    ${i}
                </button>
            `;
        }

        paginationDiv.innerHTML = `
            <div class="flex flex-1 justify-between sm:hidden">
                <button onclick="window.customerListManager.loadCustomers('${data.previous}')" ${!data.previous ? 'disabled' : ''} class="relative inline-flex items-center rounded-md border border-gray-300 bg-white px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 ${!data.previous ? 'opacity-50 cursor-not-allowed' : ''}">Anterior</button>
                <button onclick="window.customerListManager.loadCustomers('${data.next}')" ${!data.next ? 'disabled' : ''} class="relative ml-3 inline-flex items-center rounded-md border border-gray-300 bg-white px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 ${!data.next ? 'opacity-50 cursor-not-allowed' : ''}">Siguiente</button>
            </div>
            <div class="hidden sm:flex sm:flex-1 sm:items-center sm:justify-between">
                <div>
                    <p class="text-sm text-gray-700">
                        Página <span class="font-medium">${data.current_page}</span> de <span class="font-medium">${data.total_pages}</span> 
                        (<span class="font-medium">${data.count}</span> resultados totales)
                    </p>
                </div>
                <div>
                    <nav class="isolate inline-flex -space-x-px rounded-md shadow-sm" aria-label="Pagination">
                        <button onclick="window.customerListManager.loadCustomers('${data.previous}')" ${!data.previous ? 'disabled' : ''} class="relative inline-flex items-center rounded-l-md px-2 py-2 text-gray-400 ring-1 ring-inset ring-gray-300 hover:bg-gray-50 focus:z-20 focus:outline-offset-0 ${!data.previous ? 'opacity-50 cursor-not-allowed' : ''}">
                            <span class="sr-only">Anterior</span>
                            <svg class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
                                <path fill-rule="evenodd" d="M12.79 5.23a.75.75 0 01-.02 1.06L8.832 10l3.938 3.71a.75.75 0 11-1.04 1.08l-4.5-4.25a.75.75 0 010-1.08l4.5-4.25a.75.75 0 011.06.02z" clip-rule="evenodd" />
                            </svg>
                        </button>
                        
                        ${pageButtons}

                        <button onclick="window.customerListManager.loadCustomers('${data.next}')" ${!data.next ? 'disabled' : ''} class="relative inline-flex items-center rounded-r-md px-2 py-2 text-gray-400 ring-1 ring-inset ring-gray-300 hover:bg-gray-50 focus:z-20 focus:outline-offset-0 ${!data.next ? 'opacity-50 cursor-not-allowed' : ''}">
                            <span class="sr-only">Siguiente</span>
                            <svg class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
                                <path fill-rule="evenodd" d="M7.21 14.77a.75.75 0 01.02-1.06L11.168 10 7.23 6.29a.75.75 0 111.04-1.08l4.5 4.25a.75.75 0 010 1.08l-4.5 4.25a.75.75 0 01-1.06-.02z" clip-rule="evenodd" />
                            </svg>
                        </button>
                    </nav>
                </div>
            </div>
        `;
    }

    /**
     * Desactiva un cliente
     * @param {string} id - ID del cliente
     */
    async deactivateCustomer(id) {
        if (!confirm('¿Está seguro de desactivar este cliente?')) return;

        try {
            const response = await fetch(`/customers/api/customers/delete/${id}/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken')
                }
            });

            if (response.ok) {
                alert('Cliente desactivado');
                this.loadCustomers();
            } else {
                const data = await response.json();
                alert('Error: ' + data.error);
            }
        } catch (error) {
            console.error(error);
            alert('Error al desactivar cliente');
        }
    }
}

// ============================================
// INICIALIZACIÓN
// ============================================

/**
 * Función de inicialización expuesta globalmente
 */
window.initCustomerList = async function () {
    window.customerListManager = new CustomerListManager();
    await window.customerListManager.init();

    if (window.APP_CONFIG?.debug) {
        console.log('✅ Customer list module initialized');
    }
};
